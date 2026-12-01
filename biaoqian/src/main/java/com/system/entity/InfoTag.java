package com.system.entity;

import lombok.Data;
import java.util.Date;

@Data
public class InfoTag {
    private Long id;
    private Long infoId;
    private Long tagId;
    private Date createTime;
}

