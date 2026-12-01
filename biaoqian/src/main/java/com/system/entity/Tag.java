package com.system.entity;

import lombok.Data;
import java.util.Date;

@Data
public class Tag {
    private Long id;
    private String name;
    private String color;
    private Date createTime;
    private Date updateTime;
}

